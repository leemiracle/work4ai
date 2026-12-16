<!-- source: DeepWiki mcp.deepwiki.com · repo NousResearch/hermes-official-plugins · page 6 Gateway, Interop and Desktop Plugins · fetched 2026-11-16 -->

# Gateway, Interop and Desktop Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/mcp-serve.jpg](assets/mcp-serve.jpg)
- [mcp-serve/.gitignore](mcp-serve/.gitignore)
- [mcp-serve/LICENSE](mcp-serve/LICENSE)
- [mcp-serve/README.md](mcp-serve/README.md)
- [mcp-serve/__init__.py](mcp-serve/__init__.py)
- [mcp-serve/bridge.py](mcp-serve/bridge.py)
- [mcp-serve/cli.py](mcp-serve/cli.py)
- [mcp-serve/hermes_tools.py](mcp-serve/hermes_tools.py)
- [mcp-serve/plugin.yaml](mcp-serve/plugin.yaml)
- [mcp-serve/pyproject.toml](mcp-serve/pyproject.toml)
- [memory-wiki/README.md](memory-wiki/README.md)
- [memory-wiki/desktop/plugin.js](memory-wiki/desktop/plugin.js)
- [memory-wiki/package-lock.json](memory-wiki/package-lock.json)
- [memory-wiki/package.json](memory-wiki/package.json)
- [memory-wiki/plugin.yaml](memory-wiki/plugin.yaml)
- [memory-wiki/tests/desktop-entry.mjs](memory-wiki/tests/desktop-entry.mjs)
- [memory-wiki/tests/desktop-sdk-shim.mjs](memory-wiki/tests/desktop-sdk-shim.mjs)
- [memory-wiki/tests/desktop.test.mjs](memory-wiki/tests/desktop.test.mjs)
- [xchat/README.md](xchat/README.md)
- [xchat/__init__.py](xchat/__init__.py)
- [xchat/adapter.py](xchat/adapter.py)
- [xchat/api.py](xchat/api.py)
- [xchat/cli.py](xchat/cli.py)
- [xchat/crypto.py](xchat/crypto.py)
- [xchat/plugin.yaml](xchat/plugin.yaml)
- [xchat/tests/test_xchat_adapter.py](xchat/tests/test_xchat_adapter.py)
- [xchat/tests/test_xchat_api.py](xchat/tests/test_xchat_api.py)
- [xchat/tests/test_xchat_cli.py](xchat/tests/test_xchat_cli.py)

</details>



This parent page provides an overview of plugins that extend Hermes' messaging surfaces, interoperability protocols, agent configuration importers, and Desktop/Dashboard user interfaces. These components bridge external platforms, foreign agent ecosystems, and user-facing controls directly into the Hermes execution and distribution architecture.

---

## 6.1 X Chat Gateway

The X Chat Gateway plugin connects the Hermes messaging gateway to X's end-to-end encrypted direct-message system. Cryptographic operations execute locally utilizing the official Chat XDK binding (`chatxdk`), ensuring that plaintext messages and conversation keys never cross the wire unencrypted. The adapter handles bounded event polling, per-conversation persistence cursors, mention gating in group chats, and cron-triggered notification delivery.

For deep technical details on the adapter loop, API client, local cryptography lifecycle, CLI setup wizard, and delivery settings, see [X Chat Gateway](#6.1).

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["X Platform DMs"] --> B["Encrypted Event Stream"]
        B --> C["Local Adapter Loop"]
        C --> D["Chat XDK Decryption"]
    end

    subgraph "Code Entity Space"
        B --> E["XChatApi [xchat/api.py:64-359]"]
        C --> F["XChatAdapter [xchat/adapter.py:1-193]"]
        D --> G["XChatCrypto [xchat/crypto.py:93-369]"]
        F --> H["cli.py Setup Command [xchat/cli.py:93-134]"]
    end
```

**Sources:** `xchat/adapter.py:1-193]`, `xchat/api.py:64-359]`, `xchat/crypto.py:93-369]`, `xchat/cli.py:93-134]`, `xchat/plugin.yaml:1-94]`

---

## 6.2 MCP Serve

The MCP Serve plugin enables Hermes to run itself as a Model Context Protocol (MCP) server communicating over standard input/output (`stdio`). By wrapping the agent core, it exposes Hermes conversation tools and execution loops to external agent hosts and IDE extensions. The bridge architecture maps external MCP tool calls directly into internal Hermes tool handlers.

For details on the stdio bridge implementation, tool exposure configuration, and conversation management primitives, see [MCP Serve](#6.2).

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["External MCP Host"] --> B["Stdio JSON-RPC"]
        B --> C["Hermes MCP Bridge"]
    end

    subgraph "Code Entity Space"
        B --> D["bridge.py [mcp-serve/bridge.py]"]
        C --> E["hermes_tools.py [mcp-serve/hermes_tools.py]"]
        D --> F["cli.py Entrypoint [mcp-serve/cli.py]"]
    end
```

**Sources:** `mcp-serve/bridge.py]`, `mcp-serve/hermes_tools.py]`, `mcp-serve/cli.py]`, `mcp-serve/plugin.yaml]`

---

## 6.3 Agent Importers

The Agent Importers package provides migration and synchronization tooling via the `hermes import-agent` command. It supports parsing configurations, prompts, and memory structures from alternative agent runtimes (such as OpenClaw, Claude Code, Codex, and Cursor). The import pipeline enforces strict secret-handling policies to prevent accidental credential leakage during state migration.

For implementation specifics regarding manifest ingestion, synchronization workflows, migration skills, and CLI flags, see [Agent Importers](#6.3).

**Sources:** `memory-wiki/plugin.yaml:1-13]` (structural reference for plugin manifests)

---

## 6.4 Desktop Plugins: Memory Wiki and Accent Picker

The Desktop and Dashboard UI plugin collection extends the Hermes administrative interface and native client application. The **Memory Wiki** plugin mounts a backend FastAPI router that reads session history deterministically from local SQLite databases (`state.db`) via `SessionDB` without executing LLM calls or writing records [memory-wiki/README.md:1-15](). It powers both the web dashboard tab and the native ESM Desktop plugin (`desktop/plugin.js`) [memory-wiki/README.md:100-111](). Additionally, the **Accent Picker** provides a live OKLCH status-bar color customizer.

For architecture, REST endpoint schemas, ESM client integration, and test harness details, see [Desktop Plugins: Memory Wiki and Accent Picker](#6.4).

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Dashboard / Desktop UI"] --> B["REST API Request"]
        B --> C["Memory Wiki Core Aggregation"]
    end

    subgraph "Code Entity Space"
        B --> D["FastAPI Router [memory-wiki/dashboard/plugin_api.py]"]
        C --> E["SessionDB Aggregator [memory-wiki/dashboard/memory_wiki_core.py]"]
        A --> F["ESM Desktop Plugin [memory-wiki/desktop/plugin.js]"]
    end
```

**Sources:** `memory-wiki/plugin.yaml:1-13]`, `memory-wiki/README.md:1-136]`, `memory-wiki/dashboard/plugin_api.py]`, `memory-wiki/dashboard/memory_wiki_core.py]`, `memory-wiki/desktop/plugin.js]`

---

